import Foundation
import TelegramCore

/// Xgarm does not request or display sponsored posts in News feeds.
final class NewsFeedAdsModel {
    private(set) var placedAds: [NewsAdIdentity: NewsFeedAd] = [:]
    var updated: (() -> Void)?

    init(engine: TelegramEngine, feed: EngineFeedSponsoredMessagesFeed) {}

    func releaseRequests() {}
    func refresh() {}
    func clearShown() {}
    func remove(opaqueId: Data) -> Bool { return false }
    func markShown(opaqueId: Data) {}

    func ads(posts: [AnyHashable], debugFixture: () -> NewsFeedAd?) -> [AnyHashable: NewsFeedAd] {
        self.placedAds = [:]
        return [:]
    }
}
